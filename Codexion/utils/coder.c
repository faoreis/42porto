/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   coder.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:29:49 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:29:51 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	compile(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	pthread_mutex_lock(&coder->state_mutex);
	coder->last_compile_start = ft_now_ms();
	pthread_mutex_unlock(&coder->state_mutex);
	ft_log(coder, "is compiling");
	ft_sleep(sim, sim->params.time_to_compile);
	pthread_mutex_lock(&coder->state_mutex);
	coder->compiles_done++;
	pthread_mutex_unlock(&coder->state_mutex);
}

static void	single_coder(t_coder *coder)
{
	ft_log(coder, "has taken a dongle");
	ft_sleep(coder->sim, coder->sim->params.time_to_burnout);
}

void	*ft_coder_routine(void *arg)
{
	t_coder	*coder;
	t_sim	*sim;

	coder = arg;
	sim = coder->sim;
	if (coder->second == NULL)
	{
		single_coder(coder);
		return (NULL);
	}
	if (coder->id % 2 == 0)
		ft_sleep(sim, (sim->params.time_to_compile + 1) / 2);
	while (ft_take_dongles(coder))
	{
		compile(coder);
		ft_log(coder, "is debugging");
		ft_release_dongles(coder);
		ft_sleep(sim, sim->params.time_to_debug);
		ft_log(coder, "is refactoring");
		ft_sleep(sim, sim->params.time_to_refactor);
	}
	return (NULL);
}
